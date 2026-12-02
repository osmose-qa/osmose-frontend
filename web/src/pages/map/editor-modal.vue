<template>
  <div>
    <h1><translate>Save changeset</translate></h1>
    <div v-if="status == 'save'">
      <form id="editor_save_form">
        <div class="form-group">
          <label for="editor-modify-count">
            <translate>Number of objects</translate>
          </label>
          <input
            id="editor-modify-count"
            type="text"
            readonly
            class="form-control-plaintext"
            :value="edition_stack.length"
          />
        </div>
        <div>
          <label for="editor-modify-count">
            <translate>Objects edited</translate>
          </label>
          <ol v-if="objects.length" class="object-list">
            <li
              v-for="(object, index) in objects"
              :key="index"
              class="object-line"
            >
              <div>
                <a @click="toggle(index)" href="javascript:void(0)">
                  {{ expanded === index ? '▲' : '▼' }}
                </a>
                {{ object.type }} {{ object.id }}
                <a
                  href="#"
                  class="object-remove"
                  @click.stop.prevent="remove(index)"
                >
                  ×
                </a>
              </div>
              <template v-if="expanded === index">
                <div v-for="tag in object.allTags" :key="tag.key">
                  <b>{{ tag.key }}</b> = {{ tag.value }}
                </div>
              </template>
              <template v-else>
                <span
                  v-for="tag in object.tags"
                  :key="tag.key"
                >
                  {{ tag.key }}={{ tag.value }}
                </span>
                <span v-if="object.name">name={{object.name}}</span>
              </template>
            </li>
          </ol>
        </div>
        <div class="form-group">
          <label for="comment">
            <translate>Comment</translate>
          </label>
          <input
            id="comment"
            v-model="comment"
            class="form-control"
            type="text"
          />
        </div>
        <div class="form-group">
          <label for="source">
            <translate>Source</translate>
          </label>
          <input
            id="source"
            v-model="source"
            class="form-control"
            type="text"
          />
        </div>
        <div class="form-group">
          <label for="type">
            <translate>Type</translate>
          </label>
          <input id="type" v-model="type" class="form-control" type="text" />
        </div>
        <div class="form-check">
          <input
            id="reuse_changeset"
            v-model="reuse_changeset"
            class="form-check-input"
            type="checkbox"
          />
          <label class="form-check-label" for="reuse_changeset">
            <translate>Reuse changeset</translate>
          </label>
        </div>
        <br />
        <div id="buttons">
          <button
            type="button"
            class="btn btn-secondary"
            @click="$emit('cancel')"
          >
            <translate>Cancel</translate>
          </button>
          <button
            type="button"
            class="btn btn-primary"
            :disabled="objects.length === 0"
            @click="save()"
          >
            <translate>Save</translate>
          </button>
        </div>
      </form>
    </div>
    <div v-if="status == 'upload'">
      <center>
        <img src="~../../../static/images/throbbler.gif" alt="downloading" />
      </center>
    </div>
    <div v-if="status == 'error'">
      {{ error }}
      <br />
      <div id="buttons">
        <button
          type="button"
          class="btn btn-secondary"
          @click="$emit('cancel')"
        >
          <translate>Cancel</translate>
        </button>
      </div>
    </div>
  </div>
</template>

<script lang="ts">
import Vue, { PropType } from 'vue'

import { Elem } from '../../types'

const OBJECT_KEYS = [
  'aerialway',
  'aeroway',
  'amenity',
  'barrier',
  'boundary',
  'craft',
  'emergency',
  'geological',
  'healthcare',
  'highway',
  'historic',
  'landuse',
  'leisure',
  'man_made',
  'military',
  'natural',
  'office',
  'place',
  'power',
  'public_transport',
  'railway',
  'route',
  'shop',
  'telecom',
  'tourism',
  'water',
  'waterway',
]

interface DisplayTag {
  key: string
  value: string
}

interface DisplayObject {
  type: string
  id: string
  name: string
  tags: DisplayTag[]
  allTags: DisplayTag[]
}

export default Vue.extend({
  props: {
    edition_stack: {
      type: Array as PropType<Elem[]>,
      required: true,
    },
  },

  data(): {
    comment: string
    source: string
    type: 'fix'
    reuse_changeset: boolean
    status: 'upload' | 'save' | 'error'
    error?: string
    expanded: number | null
  } {
    return {
      comment: this.$t('Fixed with Osmose'),
      source: '',
      type: 'fix',
      reuse_changeset: true,
      status: 'save',
      error: null,
      expanded: null,
    }
  },

  computed: {
    objects(): DisplayObject[] {
      return this.edition_stack.map((elem) => {
        const tags = elem.tags as unknown as { [key: string]: string }
        return {
          type: elem.type,
          id: elem.id,
          name: tags.name || '',
          tags: Object.entries(tags)
            .filter(([key]) => OBJECT_KEYS.includes(key))
            .map(([key, value]) => ({ key, value })),
          allTags: Object.entries(tags).map(([key, value]) => ({
            key,
            value,
          })),
        }
      })
    },
  },

  methods: {
    toggle(index: number): void {
      this.expanded = this.expanded === index ? null : index
    },

    remove(index: number): void {
      this.$emit('remove', index)
      if (this.expanded === index) {
        this.expanded = null
      } else if (this.expanded !== null && this.expanded > index) {
        this.expanded -= 1
      }
    },

    save() {
      this.status = 'upload'
      fetch(API_URL + '/en/editor/save', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          tag: {
            comment: this.comment,
            source: this.source,
            type: this.type,
          },
          reuse_changeset: this.reuse_changeset,
          modify: this.edition_stack,
        }),
      })
        .then((response) => {
          if (response.ok) {
            this.$emit('saved')
          } else {
            this.status = 'error'
            this.error = `${response.status} ${response.statusText}`
          }
        })
        .catch((error) => {
          this.status = 'error'
          this.error = error
        })
    },
  },
})
</script>

<style scoped>
#buttons {
  float: right;
}

.object-list {
  max-height: 10rem;
  overflow-y: auto;
  border: solid 1px gray;
}

.object-remove {
  display: inline-block;
  width: 5%;
  text-decoration: none;
  text-align: center;
  border-radius: 50%;
  background: #fbb;
}
</style>
